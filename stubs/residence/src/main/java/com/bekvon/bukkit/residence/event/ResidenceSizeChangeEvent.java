package com.bekvon.bukkit.residence.event;

import com.bekvon.bukkit.residence.protection.CuboidArea;
import org.bukkit.event.HandlerList;

public class ResidenceSizeChangeEvent extends CancellableResidencePlayerEvent {
    public CuboidArea getOldArea() {
        throw new UnsupportedOperationException();
    }

    public CuboidArea getNewArea() {
        throw new UnsupportedOperationException();
    }

    public static HandlerList getHandlerList() {
        throw new UnsupportedOperationException();
    }
}
