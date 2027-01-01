package com.bekvon.bukkit.residence.event;

import com.bekvon.bukkit.residence.protection.CuboidArea;
import org.bukkit.event.HandlerList;

public class ResidenceCreationEvent extends CancellableResidencePlayerEvent {
    public CuboidArea getPhysicalArea() {
        throw new UnsupportedOperationException();
    }

    public static HandlerList getHandlerList() {
        throw new UnsupportedOperationException();
    }
}
